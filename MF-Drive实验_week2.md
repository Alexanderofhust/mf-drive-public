# MF-Drive实验

12.14

实验1，参考QwenDrive方法，在去噪前初始Query和每层flow matching block后以FiLM方式加入历史轨迹、导航、Vec、Acc信息；并替换视觉头为DINOv3 large

补充实验：mask掉其他信息，只用CoT信息训Action的pretrain 10epoch

下列实验所有指标均↑

（1）navsim评测结果

| 实验                                     | checkpoint | PDMS      | NC    | DAC   | EP    | TTC   | Comf |
| :--------------------------------------- | :--------- | :-------- | :---- | :---- | :---- | :---- | :--- |
| action only                              | ep030      | 0.831     | 0.978 | 0.909 | 0.789 | 0.924 | 1    |
| action only                              | ep70       | **0.841** | 0.980 | 0.910 | 0.797 | 0.945 | 1    |
| 解冻 text_ffn                            | ep030      | 0.822     | 0.987 | 0.890 | 0.795 | 0.929 | 1    |
| 解冻 text_ffn，双阶段，pretrain 只有 CoT | ep 100     | 0.788     | 0.977 | 0.856 | 0.759 | 0.927 | 1    |
| 独立CoT ffn                              | ep 100     | 0.801     | 0.976 | 0.876 | 0.775 | 0.921 | 1    |

分析：

1.在navsim场景下，CoT能力对开环评测收益小

2.mask掉其他信息，只用CoT信息训Action的pretrain后，整体能力下降

3.观察通过可视化观察轨迹，在直行的导航指令下，若历史轨迹有左转倾向，则最终轨迹轨迹错误变为左转，说明当前架构下his traj会short cut掉导航等信息，后续计划将his traj信息不注入FiLM模块，只进initial query。



（2）闭环评测结果

hugsim

| 模型              | easy     | medium   | hard     | extreme  | HD-Score |
| :---------------- | :------- | :------- | :------- | :------- | :------- |
| DrivoR            | **78.0** | 29.1     | 20.0     | 14.1     | 32.5     |
| DriveWLA          | 73.9     | **47.9** | 31.4     | **15.9** | **41.5** |
| Action only, 70ep | 44.3     | 23.2     | 22.0     | 7.5      | 24.1     |
| text FFN 30ep     | 73.3     | 34.5     | **39.7** | 0.9      | 38.3     |

解冻text FFN，对闭环场景收益显著



（3）使用GLM5.3，对CoT质量进行打分

| checkpoint                            | 感知 P | 关联 C | 决策 D | CoT 打分 |
| :------------------------------------ | :----- | :----- | :----- | :------- |
| QwenDrive                             | 89.5   | 91.4   | 89.7   | **90.2** |
| only cot pretrained, 解冻 text，ep040 | 61.7   | 63.0   | 81.1   | 68.6     |
| only cot pretrained, 解冻 text，ep070 | 54.6   | 56.2   | 77.3   | 62.7     |
| 解冻 CoT，epoch70                     | 67.7   | 69.9   | 81.5   | 72.7     |
| CoT FFN epoch140                      | 68.1   | 60.5   | 78.4   | 69.0     |

only cot pretrain对CoT能力的学习也会带来损失，且在当前数据量下，text FFN分支会产生过拟合（epoch增加，质量反而下降，且出现幻觉）



（4）分析Action FFN对CoT chunk的Attention mass

| 实验                  | mass 值 |
| :-------------------- | :------ |
| 解冻 text FFN，单阶段 | 0.324   |
| 双阶段，epoch 30      | 0.234   |
| 双阶段，epoch 100     | 0.208   |
| CoT FFN               | 0.105   |

only cot pretrain对CoT的attn mass值反而带来损失，且随epoch增加，Attn mass值会下降



后续计划：

1.新增CoT FFN的实验结果已出（在公司电脑上，考完试周二回深圳可查看）

2.考虑使用驾驶QA数据，对text FFN做一组预训练，防止在CoT数据上过拟合

用navsim QA ，选取32token之内的Answer数据训，10epoch,loss有所下降但梯度不下降

需要讨论：目前CoT chunk设置为8 token*4，但驾驶QA数据有大量大于32token的 gt Answer，是否可以增加chunk数

3.FiLM部分去除his traj信息，并对所有自车信息做drop out

4.继续推进闭环场景下CoT继承机制的实验